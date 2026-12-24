// java-kind: library

package com.example;

import java.util.function.DoubleConsumer;

public class IfaceDoubleConsumer {
    DoubleConsumer make() {
        return new DoubleConsumer() {
            @Override
            public void accept(double a) {
            }
        };
    }
}
