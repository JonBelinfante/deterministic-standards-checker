// java-kind: library

package com.example;

public class LoopVariable {
    String mark(String[] parts) {
        String last = "";
        for (String part : parts) {
            part += "x";
            last = part;
        }
        return last;
    }
}
