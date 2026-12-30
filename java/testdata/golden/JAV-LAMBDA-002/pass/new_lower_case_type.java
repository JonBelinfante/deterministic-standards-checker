// java-kind: library

package com.example;

import java.util.function.Function;

public class NewLowerCaseType {
    static class box {
        box(String s) {
        }
    }

    Function<String, box> maker() {
        return x -> new box(x);
    }
}
