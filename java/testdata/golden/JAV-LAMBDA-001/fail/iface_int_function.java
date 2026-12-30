// java-kind: library

package com.example;

import java.util.function.IntFunction;

public class IfaceIntFunction {
    IntFunction<String> make() {
        return new IntFunction<String>() {
            @Override
            public String apply(int a) {
                return "x";
            }
        };
    }
}
