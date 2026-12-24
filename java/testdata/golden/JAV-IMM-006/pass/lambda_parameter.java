// java-kind: library

package com.example;

import java.util.Optional;
import java.util.function.Consumer;

public class LambdaParameter {
    public void run() {
        Consumer<Optional<String>> consumer = (Optional<String> value) -> {
            value.ifPresent(System.out::println);
        };
        consumer.accept(Optional.empty());
    }
}
