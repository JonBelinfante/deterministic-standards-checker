// java-kind: library

package com.example;

import java.util.function.Function;

public class ShadowParamByLocal {
    Function<String, String> make(String text) {
        return new Function<String, String>() {
            @Override
            public String apply(String a) {
                String text = a;
                return text;
            }
        };
    }
}
