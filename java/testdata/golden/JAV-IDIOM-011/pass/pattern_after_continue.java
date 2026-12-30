// java-kind: library

package com.example;

public class PatternAfterContinue {
    private String text = "";

    void join(Object[] values) {
        for (Object value : values) {
            if (!(value instanceof String text)) {
                continue;
            }
            text += "x";
        }
    }
}
