// java-kind: library

package com.example;

public class CaseLabel {
    String describe(int code) {
        return switch (code) {
            case 404 -> "missing";
            case 500, 503 -> "failed";
            default -> "other";
        };
    }
}
