// java-kind: library

package com.example;

import java.util.function.Function;

public class PatternVariableClosed {
    Function<String, String> make(Object o) {
        if (o instanceof String s) {
            o.toString();
        }
        return new Function<String, String>() {
            @Override
            public String apply(String s) {
                return s;
            }
        };
    }
}
