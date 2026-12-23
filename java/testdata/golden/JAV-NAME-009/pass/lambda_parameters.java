// java-kind: library

package com.example;

import java.util.Comparator;
import java.util.function.IntUnaryOperator;

public class LambdaParameters {
    private final Comparator<String> order = (a, b) -> a.compareTo(b);
    private final IntUnaryOperator twice = x -> x * 2;
    private final IntUnaryOperator next = (int y) -> y + 1;
}
