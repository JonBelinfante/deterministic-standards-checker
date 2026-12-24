// java-kind: library

package com.example;

public enum EnumConstantArgument {
    LOW(10),
    HIGH(20);

    private final int weight;

    EnumConstantArgument(int weight) {
        this.weight = weight;
    }
}
