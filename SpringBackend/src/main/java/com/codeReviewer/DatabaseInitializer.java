package com.codeReviewer;

import org.springframework.boot.CommandLineRunner;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.stereotype.Component;

import javax.sql.DataSource;
import java.sql.Connection;
import java.sql.DatabaseMetaData;

@Component
public class DatabaseInitializer implements CommandLineRunner {

    private final JdbcTemplate jdbcTemplate;
    private final DataSource dataSource;

    public DatabaseInitializer(JdbcTemplate jdbcTemplate, DataSource dataSource) {
        this.jdbcTemplate = jdbcTemplate;
        this.dataSource = dataSource;
    }

    @Override
    public void run(String... args) {
        System.out.println("Verifying database schema initialization...");
        
        try (Connection connection = dataSource.getConnection()) {
            DatabaseMetaData metaData = connection.getMetaData();
            String dbProductName = metaData.getDatabaseProductName().toLowerCase();
            System.out.println("Connected Database Engine: " + dbProductName);

            // If running on PostgreSQL, ensure TEXT column types
            if (dbProductName.contains("postgres")) {
                migratePostgresColumn("code");
                migratePostgresColumn("processed_text");
                migratePostgresColumn("analysis_result");
                migratePostgresColumn("additional_information");
            } else {
                System.out.println("Using " + dbProductName + " - schema handled automatically by Hibernate.");
            }
        } catch (Exception e) {
            System.out.println("Database initialization notice: " + e.getMessage());
        }
    }

    private void migratePostgresColumn(String columnName) {
        try {
            jdbcTemplate.execute("ALTER TABLE test_entity ALTER COLUMN " + columnName + " TYPE TEXT");
            System.out.println("Migrated column '" + columnName + "' to TEXT");
        } catch (Exception e) {
            System.out.println("Column '" + columnName + "' migration note: " + e.getMessage());
        }
    }
}
