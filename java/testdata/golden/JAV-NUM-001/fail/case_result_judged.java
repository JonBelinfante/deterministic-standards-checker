// java-kind: library

package com.example;

public class CaseResultJudged {
    int code(String name) {
        return switch (name) {
            case "missing" -> 404;
            default -> 0;
        };
    }
}
