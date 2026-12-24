// java-kind: library

package com.example;

import java.util.function.Function;

public class PatternVariableCase {
    Function<String, String> make(Object o) {
        switch (o) {
            case String f -> {
                return new Function<String, String>() {
                    @Override
                    public String apply(String f) {
                        return f;
                    }
                };
            }
            default -> {
                return null;
            }
        }
    }
}
