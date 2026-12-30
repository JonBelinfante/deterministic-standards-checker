// java-kind: library

package com.example;

public enum EnumArgumentExpressionJudged {
    LOW(scale(7));

    private final int weight;

    EnumArgumentExpressionJudged(int weight) {
        this.weight = weight;
    }

    private static int scale(int value) {
        return value;
    }
}
