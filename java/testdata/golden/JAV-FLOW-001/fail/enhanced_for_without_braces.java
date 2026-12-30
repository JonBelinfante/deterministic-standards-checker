// java-kind: library

package com.example;

public class EnhancedForWithoutBraces {
    void run(int[] values) {
        for (int value : values)
            step(value);
    }

    void step(int value) {
    }
}
