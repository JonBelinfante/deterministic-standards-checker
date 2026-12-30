// java-kind: library

package com.example;

import java.util.function.UnaryOperator;

public class IfaceUnaryOperator {
    UnaryOperator<String> make() {
        return new UnaryOperator<String>() {
            @Override
            public String apply(String a) {
                return a;
            }
        };
    }
}
