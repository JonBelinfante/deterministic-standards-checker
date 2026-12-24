// java-kind: library

package com.example;

import java.util.function.Function;

public class SwitchArrowLocal {
    Function<String, String> make(int n) {
        switch (n) {
            case 1 -> {
                String text = "x";
                step();
            }
            case 2 -> {
                return new Function<String, String>() {
                    @Override
                    public String apply(String text) {
                        return text;
                    }
                };
            }
            default -> {
                return null;
            }
        }
        return null;
    }

    void step() {
    }
}
