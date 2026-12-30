// java-kind: library

package com.example;

public class LongPlainChain {
    String text(StringBuilder builder) {
        return builder.append("a")
                .append("b")
                .append("c")
                .append("d")
                .append("e")
                .append("f")
                .append("g")
                .append("h")
                .reverse()
                .toString();
    }
}
