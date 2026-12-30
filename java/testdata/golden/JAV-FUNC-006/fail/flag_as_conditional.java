// java-kind: library

package com.example;

public class FlagAsConditional {
    String render(boolean compact) {
        String label = compact ? "short" : "long";
        return label;
    }
}
