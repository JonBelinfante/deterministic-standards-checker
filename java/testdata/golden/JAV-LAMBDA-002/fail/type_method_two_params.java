// java-kind: library

package com.example;

import java.util.function.BinaryOperator;

public class TypeMethodTwoParams {
    BinaryOperator<Integer> larger() {
        return (a, b) -> Math.max(a, b);
    }
}
