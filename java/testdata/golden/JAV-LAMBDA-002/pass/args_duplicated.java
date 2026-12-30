// java-kind: library

package com.example;

import java.util.function.UnaryOperator;

public class ArgsDuplicated {
    UnaryOperator<Integer> same() {
        return x -> Math.max(x, x);
    }
}
