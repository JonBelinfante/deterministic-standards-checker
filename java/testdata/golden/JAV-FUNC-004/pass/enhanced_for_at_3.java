// java-kind: library

package com.example;

public class EnhancedForAt3 {
    void run(int[] values) {
        for (int value : values) {
            if (value > 1) {
                if (value > 2) {
                    step();
                }
            }
        }
    }

    void step() {
    }
}
