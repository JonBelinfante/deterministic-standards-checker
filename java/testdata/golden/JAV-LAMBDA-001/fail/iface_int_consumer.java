// java-kind: library

package com.example;

import java.util.function.IntConsumer;

public class IfaceIntConsumer {
    IntConsumer make() {
        return new IntConsumer() {
            @Override
            public void accept(int a) {
            }
        };
    }
}
