// java-kind: library

package com.example;

public class CaseLabelExpressionJudged {
    String describe(int code) {
        return switch (code) {
            case 7 + 1 -> "eight";
            default -> "other";
        };
    }
}
