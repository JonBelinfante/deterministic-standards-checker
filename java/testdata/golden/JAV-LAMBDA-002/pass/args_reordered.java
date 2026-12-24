// java-kind: library

package com.example;

import java.util.function.BinaryOperator;

public class ArgsReordered {
    BinaryOperator<Integer> larger() {
        return (a, b) -> Math.max(b, a);
    }
}
