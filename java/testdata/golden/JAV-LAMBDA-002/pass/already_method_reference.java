// java-kind: library

package com.example;

import java.util.function.Function;

public class AlreadyMethodReference {
    Function<String, Integer> parser() {
        return Integer::parseInt;
    }
}
