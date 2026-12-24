// java-kind: library

package com.example;

import java.util.function.Function;

public class DifferentLocal {
    Function<String, String> make() {
        String text = "x";
        return new Function<String, String>() {
            @Override
            public String apply(String a) {
                String result = a + text;
                return result;
            }
        };
    }
}
