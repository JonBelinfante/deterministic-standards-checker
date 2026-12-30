// java-kind: library

package com.example;

import java.util.function.Consumer;

public class IfaceConsumer {
    Consumer<String> make() {
        return new Consumer<String>() {
            @Override
            public void accept(String a) {
            }
        };
    }
}
