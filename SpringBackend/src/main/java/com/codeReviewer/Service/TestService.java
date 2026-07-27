package com.codeReviewer.Service;

import com.codeReviewer.DTO.PayloadRequestDTO;
import com.codeReviewer.Entity.TestEntity;
import com.codeReviewer.Repository.TestRepository;
import org.jspecify.annotations.NonNull;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.core.io.ByteArrayResource;
import org.springframework.http.HttpEntity;
import org.springframework.http.HttpHeaders;
import org.springframework.http.MediaType;
import org.springframework.stereotype.Service;
import org.springframework.util.LinkedMultiValueMap;
import org.springframework.util.MultiValueMap;
import org.springframework.web.client.RestTemplate;
import org.springframework.web.multipart.MultipartFile;

import java.util.List;
import java.util.Map;

@Service
public class TestService {

    private final TestRepository testRepository;

    @Autowired
    TestService(TestRepository testRepository) {
        this.testRepository = testRepository;
    }

//    This function automatically show all the document present in the DB

    public List<TestEntity> showAllCodeForUser(String userEmail) {
        return testRepository.findByUserEmail(userEmail);
    }


    //    2.
    public String processAndSave(PayloadRequestDTO dto, String userEmail) {
        // 1. Format the text for LangChain
        TestEntity entity = getTestEntity(dto);
        entity.setUserEmail(userEmail);

        // 3. Save to PostgreSQL
        TestEntity savedEntity = testRepository.save(entity);

        // 4. Send to LangChain (Python/FastAPI)
        try {
            RestTemplate restTemplate = new RestTemplate();
            String pythonApiUrl = "http://localhost:8000/api/ingest";

            // We send the 'savedEntity' because it now contains your processedText!
            String response = restTemplate.postForObject(pythonApiUrl, savedEntity, String.class);
            System.out.println("Successfully sent to LangChain: " + response);

            // Save the analysis results returned from Python back to the PostgreSQL database
            savedEntity.setAnalysisResult(response);
            testRepository.save(savedEntity);

            // 2. Return the Python response back to the Controller
            return response;

        } catch (Exception e) {
            System.out.println("Failed to send to LangChain: " + e.getMessage());
            // Create a fallback analysis result in case Python is down, so the frontend doesn't break
            String fallbackResponse = "{"
                    + "\"code\": \"" + dto.getCode().replace("\\", "\\\\").replace("\"", "\\\"").replace("\n", "\\n").replace("\r", "") + "\","
                    + "\"highlights\": [],"
                    + "\"issues\": [{"
                    + "  \"id\": \"fallback-err\","
                    + "  \"agent\": \"System\","
                    + "  \"severity\": \"warning\","
                    + "  \"line\": 1,"
                    + "  \"title\": \"LangChain Offline\","
                    + "  \"description\": \"Could not reach LangChain Python backend. Review is generated as offline fallback. Error: " + e.getMessage().replace("\"", "\\\"") + "\","
                    + "  \"oldCode\": \"\","
                    + "  \"newCode\": \"\""
                    + "}],"
                    + "\"metrics\": {\"security\": 0, \"bugs\": 0, \"quality\": 0, \"improvements\": 1}"
                    + "}";
            savedEntity.setAnalysisResult(fallbackResponse);
            testRepository.save(savedEntity);
            return fallbackResponse;
        }
    }

    /**
     * Handles uploaded files (PDF, Screenshot, or Code file):
     * 1. Packages the file as multipart/form-data using ByteArrayResource.
     * 2. Sends it to Python FastAPI (/api/ingest-file) for extraction, RAG indexing, and LLM review.
     * 3. Persists the review result in the database under the user's email for History/Dashboard.
     */
    public String processAndSaveFile(MultipartFile file, String userEmail) {
        String providedId = "UPLOAD_" + System.currentTimeMillis();
        String fileName = file.getOriginalFilename() != null ? file.getOriginalFilename() : "uploaded_file";
        try {
            RestTemplate restTemplate = new RestTemplate();
            String pythonUploadUrl = "http://localhost:8000/api/ingest-file";

            // Set Content-Type to multipart/form-data so FastAPI's UploadFile can parse it
            HttpHeaders headers = new HttpHeaders();
            headers.setContentType(MediaType.MULTIPART_FORM_DATA);

            // Wrap file bytes with original filename so Python knows if it's .pdf, .png, .java, etc.
            ByteArrayResource fileResource = new ByteArrayResource(file.getBytes()) {
                @Override
                public String getFilename() {
                    return fileName;
                }
            };

            MultiValueMap<String, Object> body = new LinkedMultiValueMap<>();
            body.add("file", fileResource);
            body.add("providedId", providedId);

            // Call Python AI & RAG backend
            HttpEntity<MultiValueMap<String, Object>> requestEntity = new HttpEntity<>(body, headers);
            String response = restTemplate.postForObject(pythonUploadUrl, requestEntity, String.class);

            // Save review metadata and JSON output to H2/PostgreSQL for History tracking
            TestEntity entity = new TestEntity();
            entity.setProvidedId(providedId);
            entity.setUserEmail(userEmail);
            entity.setAdditionalInformation("fileName: " + fileName);
            entity.setCode("[Uploaded file: " + fileName + "]");
            entity.setProcessedText("[Uploaded file: " + fileName + "]");
            entity.setAnalysisResult(response);
            testRepository.save(entity);

            return response;
        } catch (Exception e) {
            throw new RuntimeException("File RAG analysis failed: " + e.getMessage(), e);
        }
    }

    /**
     * Forwards follow-up Q&A requests (question + current code + detected issues)
     * to the Python RAG Q&A endpoint (/api/query).
     */
    public String queryRag(Map<String, Object> queryPayload) {
        RestTemplate restTemplate = new RestTemplate();
        String pythonQueryUrl = "http://localhost:8000/api/query";
        return restTemplate.postForObject(pythonQueryUrl, queryPayload, String.class);
    }

    private static @NonNull TestEntity getTestEntity(PayloadRequestDTO dto) {
        String plainTextForAI = "[Code Review Document]\n" +
                "ID: " + dto.getProvidedId() + "\n" +
                "Code Snippet: " + dto.getCode() + "\n" +
                "Context: " + dto.getAdditionalInformation();

        // 2. Map to your Database Entity
        TestEntity entity = new TestEntity();
        entity.setProvidedId(dto.getProvidedId());
        entity.setCode(dto.getCode());
        entity.setAdditionalInformation(dto.getAdditionalInformation());
        entity.setProcessedText(plainTextForAI);
        return entity;
    }
}
