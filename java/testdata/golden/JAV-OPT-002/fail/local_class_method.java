// java-kind: library

package com.example;

public class LocalClassMethod {
    public String describe() {
        class Loader {
            String load() {
                return null;
            }
        }
        return new Loader().toString();
    }
}
