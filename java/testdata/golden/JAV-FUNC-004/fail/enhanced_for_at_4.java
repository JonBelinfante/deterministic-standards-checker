// java-kind: library

package com.example;

public class EnhancedForAt4 {
    void run(int[] values) {
        for (int value : values) {
            if (value > 1) {
                if (value > 2) {
                    if (value > 3) {
                        step();
                    }
                }
            }
        }
    }

    void step() {
    }
}
