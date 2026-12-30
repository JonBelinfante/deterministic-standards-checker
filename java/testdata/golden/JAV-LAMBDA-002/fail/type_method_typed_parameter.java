// java-kind: library

package com.example;

import java.util.function.Function;

public class TypeMethodTypedParameter {
    Function<String, Integer> parser() {
        return (String s) -> Integer.parseInt(s);
    }
}
