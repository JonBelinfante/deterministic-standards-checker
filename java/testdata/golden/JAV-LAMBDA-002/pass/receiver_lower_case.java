// java-kind: library

package com.example;

import java.util.List;
import java.util.function.Consumer;

public class ReceiverLowerCase {
    private List<String> values;

    Consumer<String> adder() {
        return x -> values.add(x);
    }
}
