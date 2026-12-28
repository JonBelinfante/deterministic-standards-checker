// java-kind: library

package com.example;

public class OtherReceiverType {
    public String run(Token token) {
        return token.toLowerCase();
    }

    private interface Token {
        String toLowerCase();
    }
}
