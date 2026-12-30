// java-kind: library

package com.example;

public class Annotated {
    @Deprecated
    public int old;

    @Deprecated(since = "1")
    public static int counter;
}
