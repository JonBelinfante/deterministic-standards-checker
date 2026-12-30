// java-kind: library

package com.example;

import java.util.function.BiFunction;
import java.util.function.UnaryOperator;

public class MethodReference {
    public Object[] run() {
        BiFunction<String, Object[], String> first = String::format;
        UnaryOperator<String> second = String::formatted;
        return new Object[] {first, second};
    }
}
