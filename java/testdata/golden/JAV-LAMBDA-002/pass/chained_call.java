// java-kind: library

package com.example;

import java.util.Optional;
import java.util.function.Function;

public class ChainedCall {
    Function<String, String> unwrap() {
        return x -> Optional.of(x).get();
    }
}
