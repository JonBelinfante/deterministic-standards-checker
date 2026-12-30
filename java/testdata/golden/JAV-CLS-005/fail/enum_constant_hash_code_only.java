// java-kind: library

package com.example;

public enum EnumConstantHashCodeOnly {
    FIRST {
        @Override
        public int hashCode() {
            return 1;
        }
    }
}
