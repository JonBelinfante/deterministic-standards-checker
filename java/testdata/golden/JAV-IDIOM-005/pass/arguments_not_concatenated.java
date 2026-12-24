// java-kind: library

package com.example;

public class ArgumentsNotConcatenated {
    String banner() {
        return String.join("alpha\n", "beta\n", "gamma\n");
    }
}
