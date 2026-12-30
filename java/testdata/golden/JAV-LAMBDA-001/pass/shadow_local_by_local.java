// java-kind: library

package com.example;

import java.util.function.Function;

public class ShadowLocalByLocal {
    Function<String, String> make() {
        String text = "x";
        return new Function<String, String>() {
            @Override
            public String apply(String a) {
                String text = a;
                return text;
            }
        };
    }
}
