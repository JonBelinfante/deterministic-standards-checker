// java-kind: library

package com.example;

import java.util.function.Function;

public class CapturesParameter {
    Function<String, String> make(String prefix) {
        return new Function<String, String>() {
            @Override
            public String apply(String a) {
                return prefix + a;
            }
        };
    }
}
