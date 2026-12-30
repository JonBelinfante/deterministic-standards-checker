// java-kind: library

package com.example;

import java.util.function.Supplier;

public class NoParametersNew {
    record Item() {
    }

    Supplier<Item> maker() {
        return () -> new Item();
    }
}
