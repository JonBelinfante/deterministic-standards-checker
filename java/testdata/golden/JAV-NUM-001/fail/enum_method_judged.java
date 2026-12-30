// java-kind: library

package com.example;

public enum EnumMethodJudged {
    LOW(10),
    HIGH(20);

    private final int weight;

    EnumMethodJudged(int weight) {
        this.weight = weight;
    }

    int scaled() {
        return weight * 10;
    }
}
