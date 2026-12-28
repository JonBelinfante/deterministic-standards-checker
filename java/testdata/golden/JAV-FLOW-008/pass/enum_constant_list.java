// java-kind: library

package com.example;

public class EnumConstantList {
    enum Mode {
        ON, OFF;
    }

    enum Level {
        LOW, HIGH;

        private int weight;
    }
}
