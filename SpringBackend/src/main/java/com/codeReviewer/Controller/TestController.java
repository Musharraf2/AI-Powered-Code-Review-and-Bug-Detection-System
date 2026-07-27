package com.codeReviewer.Controller;

import com.codeReviewer.DTO.PayloadRequestDTO;
import com.codeReviewer.Entity.TestEntity;
import com.codeReviewer.Service.TestService;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.http.ResponseEntity;
import org.springframework.security.core.annotation.AuthenticationPrincipal;
import org.springframework.security.oauth2.core.user.OAuth2User;
import org.springframework.web.bind.annotation.*;
import org.springframework.web.multipart.MultipartFile;

import java.util.List;
import java.util.Map;

/**
 * REST Controller acting as the API Gateway between the React Frontend (port 5173)
 * and our backend services (Database + Python FastAPI RAG Engine on port 8000).
 */
@RestController
@RequestMapping("/api/test")
@CrossOrigin(origins = "*", allowedHeaders = "*")
public class TestController {

    private final TestService testService;

    @Autowired
    TestController(TestService testService) {
        this.testService = testService;
    }

    /**
     * GET /api/test/showcode
     * Fetches all past code review records for the currently logged-in user (or "anonymous" in demo mode)
     * so the Dashboard and History pages can display user-isolated metrics and history.
     */
    @GetMapping("/showcode")
    private List<TestEntity> putCode(@AuthenticationPrincipal OAuth2User principal) {
        String email = principal != null ? principal.getAttribute("email") : "anonymous";
        return testService.showAllCodeForUser(email);
    }

    /**
     * POST /api/test/save
     * Accepts pasted code + metadata from the Frontend, saves it to the database (H2/PostgreSQL),
     * forwards it to Python FastAPI (/api/ingest) for RAG + AI review, and returns the JSON result.
     */
    @PostMapping(value = "/save", produces = "application/json")
    public ResponseEntity<String> saveAndIngest(@RequestBody PayloadRequestDTO dto, @AuthenticationPrincipal OAuth2User principal) {
        String email = principal != null ? principal.getAttribute("email") : "anonymous";
        String result = testService.processAndSave(dto, email);
        return ResponseEntity.ok(result);
    }

    /**
     * POST /api/test/upload
     * Accepts a multipart file (Code file, PDF, or Screenshot image), forwards it to Python
     * (/api/ingest-file) for text/OCR extraction + RAG review, saves the record, and returns the review.
     */
    @PostMapping(value = "/upload", produces = "application/json")
    public ResponseEntity<String> uploadAndAnalyze(
            @RequestParam("file") MultipartFile file,
            @AuthenticationPrincipal OAuth2User principal) {
        String email = principal != null ? principal.getAttribute("email") : "anonymous";
        String result = testService.processAndSaveFile(file, email);
        return ResponseEntity.ok(result);
    }

    /**
     * POST /api/test/query
     * Proxies follow-up user questions (along with the current code/issues) to the Python
     * RAG Q&A endpoint (/api/query) and returns the LLM's grounded answer.
     */
    @PostMapping(value = "/query", produces = "application/json")
    public ResponseEntity<String> queryRag(@RequestBody Map<String, Object> queryPayload) {
        String result = testService.queryRag(queryPayload);
        return ResponseEntity.ok(result);
    }

}
