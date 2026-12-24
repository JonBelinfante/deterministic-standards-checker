// java-kind: library

package com.example;

import java.util.function.LongConsumer;

public class IfaceLongConsumer {
    LongConsumer make() {
        return new LongConsumer() {
            @Override
            public void accept(long a) {
            }
        };
    }
}
