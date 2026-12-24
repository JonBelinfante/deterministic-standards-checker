// java-kind: library

package com.example;

import java.util.function.Function;

public class PatternVariableInstanceof {
    Function<String, String> make(Object o) {
        if (o instanceof String s) {
            return new Function<String, String>() {
                @Override
                public String apply(String s) {
                    return s;
                }
            };
        }
        return null;
    }
}
