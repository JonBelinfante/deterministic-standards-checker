// java-kind: library

package com.example;

import java.util.function.BinaryOperator;

public class IfaceBinaryOperator {
    BinaryOperator<String> make() {
        return new BinaryOperator<String>() {
            @Override
            public String apply(String a, String b) {
                return a;
            }
        };
    }
}
