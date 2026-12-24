// java-kind: library

package com.example;

import java.util.function.Function;

public class ShadowLocalByParam {
    Function<String, String> make() {
        String a = "x";
        return new Function<String, String>() {
            @Override
            public String apply(String a) {
                return a;
            }
        };
    }
}
