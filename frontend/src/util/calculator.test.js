import { add, subtract, multiply, divide } from './calculator';

// create unit tests for calculator.js using Jest and Copilot
describe('calculator', () => {
    describe('add', () => {
        it('adds two positive numbers', () => {
            expect(add(2, 3)).toBe(5);
        });
        it('adds a positive and a negative number', () => {
            expect(add(5, -2)).toBe(3);
        });
        it('adds two negative numbers', () => {
            expect(add(-4, -6)).toBe(-10);
        });
    });

    describe('subtract', () => {
        it('subtracts two positive numbers', () => {
            expect(subtract(5, 3)).toBe(2);
        });
        it('subtracts a larger number from a smaller one', () => {
            expect(subtract(3, 5)).toBe(-2);
        });
        it('subtracts negative numbers', () => {
            expect(subtract(-4, -6)).toBe(2);
        });
    });

    describe('multiply', () => {
        it('multiplies two positive numbers', () => {
            expect(multiply(2, 3)).toBe(6);
        });
        it('multiplies a positive and a negative number', () => {
            expect(multiply(4, -2)).toBe(-8);
        });
        it('multiplies two negative numbers', () => {
            expect(multiply(-3, -5)).toBe(15);
        });
        it('multiplies by zero', () => {
            expect(multiply(7, 0)).toBe(0);
        });
    });

    describe('divide', () => {
        it('divides two positive numbers', () => {
            expect(divide(6, 3)).toBe(2);
        });
        it('divides a positive number by a negative number', () => {
            expect(divide(8, -2)).toBe(-4);
        });
        it('divides two negative numbers', () => {
            expect(divide(-9, -3)).toBe(3);
        });
        it('throws error when dividing by zero', () => {
            expect(() => divide(5, 0)).toThrow("Division by zero is not allowed.");
        });
    });
});