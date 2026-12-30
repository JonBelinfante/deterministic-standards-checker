// java-kind: library

package com.example;

public class AnyArgument {
    public char run(char letter) {
        char lower = Character.toLowerCase(letter);
        return Character.toUpperCase(lower);
    }
}
