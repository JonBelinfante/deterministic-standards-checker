// java-kind: library

package com.example;

public class InTryFinally {
    String join(String[] parts) {
        String text = "";
        for (String part : parts)
            try {
                text += part;
            } finally {
                step();
            }
        for (String part : parts) {
            try {
                text += part;
            } finally {
                step();
            }
        }
        return text;
    }

    void step() {
    }
}
