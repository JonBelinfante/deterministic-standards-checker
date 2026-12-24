// java-kind: library

package com.example;

import java.util.function.Function;

public class Outer {
    class Inner {
        Inner(String s) {
        }
    }

    Function<String, Inner> maker() {
        return x -> Outer.new Inner(x);
    }
}
