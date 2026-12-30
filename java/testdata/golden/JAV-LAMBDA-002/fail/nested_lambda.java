// java-kind: library

package com.example;

import java.util.List;
import java.util.function.Function;

public class NestedLambda {
    Function<List<String>, List<Integer>> make() {
        return values -> values.stream().map(y -> Integer.parseInt(y)).toList();
    }
}
