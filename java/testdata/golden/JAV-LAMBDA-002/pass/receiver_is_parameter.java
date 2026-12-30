// java-kind: library

package com.example;

import java.util.function.UnaryOperator;

public class ReceiverIsParameter {
    UnaryOperator<String> trimmer() {
        return x -> x.trim();
    }
}
