// java-kind: library

package com.example;

import java.util.function.Function;

public class ReceiverThis {
    Function<String, String> make() {
        return x -> this.check(x);
    }

    String check(String s) {
        return s;
    }
}
