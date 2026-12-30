// java-kind: library

package com.example;

import java.util.List;

public class NullInCatch {
    public List<Integer> parse(String text) {
        try {
            return List.of(Integer.parseInt(text));
        } catch (NumberFormatException e) {
            return null;
        }
    }
}
