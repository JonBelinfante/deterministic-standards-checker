// java-kind: library

package com.example;

import java.util.function.BiConsumer;

public class IfaceBiConsumer {
    BiConsumer<String, String> make() {
        return new BiConsumer<String, String>() {
            @Override
            public void accept(String a, String b) {
            }
        };
    }
}
