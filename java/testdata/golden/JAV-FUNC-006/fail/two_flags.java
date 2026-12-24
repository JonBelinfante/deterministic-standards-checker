// java-kind: library

package com.example;

public class TwoFlags {
    void render(int size, boolean compact, boolean framed) {
        if (compact) {
            step(size);
        }
        while (!framed) {
            step(size);
        }
    }

    void step(int size) {
    }
}
