// java-kind: library

package com.example;

public class SealedModifiersInOrder {
    public abstract sealed class First permits Second {
    }

    public abstract non-sealed class Second extends First {
    }
}
