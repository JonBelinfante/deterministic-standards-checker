// java-kind: library

package com.example;

import java.util.function.BiFunction;

public class IfaceBiFunction {
    BiFunction<String, String, String> make() {
        return new BiFunction<String, String, String>() {
            @Override
            public String apply(String a, String b) {
                return a;
            }
        };
    }
}
