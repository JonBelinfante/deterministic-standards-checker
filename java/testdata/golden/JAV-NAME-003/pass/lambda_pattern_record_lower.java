// java-kind: library

package com.example;

public record LambdaPatternRecordLower(int firstPart, int secondPart) {
    void run(Object value) {
        Consumer<String> sink = text -> {
        };
        if (value instanceof String name) {
        }
    }
}
