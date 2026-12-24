// java-kind: library

package com.example;

import java.util.function.Supplier;

public class AlreadyLambda {
    Supplier<String> make() {
        return () -> "x";
    }
}
