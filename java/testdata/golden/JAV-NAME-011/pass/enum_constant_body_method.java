// java-kind: library

package com.example;

public enum EnumConstantBodyMethod {
    FIRST {
        void runTask(int x) {
        }

        String label() {
            return "first";
        }
    };
}
