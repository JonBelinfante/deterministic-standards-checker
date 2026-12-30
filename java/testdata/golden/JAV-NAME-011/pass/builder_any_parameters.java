// java-kind: library

package com.example;

public class BuilderAnyParameters {
    public static Builder builder(String name) {
        return new Builder();
    }

    public static class Builder {
    }
}
