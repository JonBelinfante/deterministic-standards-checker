// java-kind: library

package com.example;

import java.util.function.Supplier;

public class NoParametersArgument {
    Supplier<Integer> one() {
        return () -> Integer.parseInt("1");
    }
}
