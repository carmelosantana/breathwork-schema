#!/usr/bin/env python3
"""
Tests for the Breathwork Schema v0.2.0

This test suite validates:
1. The schema file itself is a valid JSON Schema
2. Example breathwork files conform to the schema
3. Edge cases and validation requirements
"""

import json
import sys
import unittest
from pathlib import Path
from typing import Dict, Any

# Import jsonschema for validation
try:
    from jsonschema import Draft202012Validator, ValidationError, SchemaError
    from jsonschema.validators import validator_for
except ImportError:
    print("Error: jsonschema library not found. Install with: pip install jsonschema")
    sys.exit(1)

# Get the project root directory
PROJECT_ROOT = Path(__file__).parent.parent
SCHEMA_PATH = PROJECT_ROOT / "schema.json"
EXAMPLES_PATH = PROJECT_ROOT / "examples"


class TestBreathworkSchema(unittest.TestCase):
    """Test suite for the Breathwork Schema validation."""
    
    @classmethod
    def setUpClass(cls):
        """Load the schema once for all tests."""
        try:
            with open(SCHEMA_PATH, 'r') as f:
                cls.schema = json.load(f)
        except FileNotFoundError:
            raise FileNotFoundError(f"Schema file not found at {SCHEMA_PATH}")
        except json.JSONDecodeError as e:
            raise ValueError(f"Invalid JSON in schema file: {e}")
    
    def test_schema_is_valid_json_schema(self):
        """Test that our schema file is itself a valid JSON Schema."""
        try:
            # Validate the schema against the JSON Schema meta-schema
            Draft202012Validator.check_schema(self.schema)
        except SchemaError as e:
            self.fail(f"Schema is not valid: {e}")
    
    def test_schema_has_required_properties(self):
        """Test that the schema has all expected top-level properties."""
        required_props = ['$schema', 'title', 'description', 'type', 'properties', 'required']
        for prop in required_props:
            self.assertIn(prop, self.schema, f"Schema missing required property: {prop}")
    
    def test_schema_version_and_metadata(self):
        """Test schema metadata is correct."""
        self.assertEqual(self.schema.get('version'), '0.2.0')
        self.assertEqual(self.schema.get('type'), 'object')
        self.assertIn('Breathwork Exercise Schema', self.schema.get('title', ''))
    
    def test_required_properties_are_defined(self):
        """Test that all required properties are defined in the schema."""
        required = self.schema.get('required', [])
        properties = self.schema.get('properties', {})
        
        for prop in required:
            self.assertIn(prop, properties, f"Required property '{prop}' not defined in properties")
    
    def test_timings_object_structure(self):
        """Test that the timings object has the correct structure."""
        timings = self.schema['properties']['timings']
        
        self.assertEqual(timings['type'], 'object')
        self.assertIn('properties', timings)
        self.assertIn('required', timings)
        
        # Check required timing properties
        self.assertEqual(set(timings['required']), {'in', 'out'})
        
        # Check all timing properties are numbers, so 5.5 seconds is allowed
        timing_props = timings['properties']
        for prop in ['in', 'out', 'hold', 'holdAfterOut']:
            self.assertIn(prop, timing_props)
            self.assertEqual(timing_props[prop]['type'], 'number')
    
    def test_category_enum_values(self):
        """Test that category has valid enum values."""
        category = self.schema['properties']['category']
        expected_categories = [
            'Relaxation', 'Energizing', 'Focus', 'Sleep', 'Stress Relief',
            'Meditation', 'Recovery', 'Performance', 'Anxiety Management', 'Other'
        ]
        
        self.assertEqual(category['type'], 'string')
        self.assertIn('enum', category)
        self.assertEqual(set(category['enum']), set(expected_categories))
    
    def test_difficulty_enum_values(self):
        """Test that difficulty has valid enum values."""
        difficulty = self.schema['properties']['difficulty']
        expected_difficulties = ['Beginner', 'Intermediate', 'Advanced']
        
        self.assertEqual(difficulty['type'], 'string')
        self.assertEqual(set(difficulty['enum']), set(expected_difficulties))


class TestBreathworkExamples(unittest.TestCase):
    """Test suite for validating example breathwork files against the schema."""
    
    @classmethod
    def setUpClass(cls):
        """Load the schema and create validator."""
        with open(SCHEMA_PATH, 'r') as f:
            schema = json.load(f)
        cls.validator = Draft202012Validator(schema)
        
        # Load all example files
        cls.examples = {}
        if EXAMPLES_PATH.exists():
            for example_file in EXAMPLES_PATH.glob("*.breath"):
                with open(example_file, 'r') as f:
                    cls.examples[example_file.name] = json.load(f)
    
    def test_all_examples_are_valid(self):
        """Test that all example files are valid according to the schema."""
        for filename, example_data in self.examples.items():
            with self.subTest(filename=filename):
                try:
                    self.validator.validate(example_data)
                except ValidationError as e:
                    self.fail(f"Example {filename} failed validation: {e.message}")
    
    def test_4_7_8_breathing_example(self):
        """Test the 4-7-8 breathing example specifically."""
        example_file = "4-7-8-breathing.breath"
        if example_file not in self.examples:
            self.skipTest(f"Example file {example_file} not found")
        
        example = self.examples[example_file]
        
        # Test specific properties
        self.assertEqual(example['id'], '4-7-8-breathing')
        self.assertEqual(example['name'], '4-7-8 Breathing')
        self.assertEqual(example['category'], 'Relaxation')
        
        # Test timings
        timings = example['timings']
        self.assertEqual(timings['in'], 4)
        self.assertEqual(timings['hold'], 7)
        self.assertEqual(timings['out'], 8)
        
        # Validate against schema
        self.validator.validate(example)
    
    def test_box_breathing_example(self):
        """Test the box breathing example specifically."""
        example_file = "box-breathing.breath"
        if example_file not in self.examples:
            self.skipTest(f"Example file {example_file} not found")
        
        example = self.examples[example_file]
        
        # Test specific properties
        self.assertEqual(example['id'], 'box-breathing')
        self.assertEqual(example['name'], 'Box Breathing')
        self.assertEqual(example['category'], 'Focus')
        
        # Test timings - box breathing should have all 4 phases
        timings = example['timings']
        self.assertEqual(timings['in'], 4)
        self.assertEqual(timings['hold'], 4)
        self.assertEqual(timings['out'], 4)
        self.assertEqual(timings['holdAfterOut'], 4)
        
        # Validate against schema
        self.validator.validate(example)


class TestBreathworkSchemaValidation(unittest.TestCase):
    """Test suite for edge cases and validation requirements."""
    
    @classmethod
    def setUpClass(cls):
        """Load the schema and create validator."""
        with open(SCHEMA_PATH, 'r') as f:
            schema = json.load(f)
        cls.validator = Draft202012Validator(schema)
    
    def test_minimal_valid_exercise(self):
        """Test that a minimal valid exercise passes validation."""
        minimal_exercise = {
            "id": "test-exercise",
            "name": "Test Exercise",
            "description": "A test exercise",
            "instructions": "Just breathe normally",
            "timings": {
                "in": 4,
                "out": 4
            },
            "cycles": 5
        }
        
        try:
            self.validator.validate(minimal_exercise)
        except ValidationError as e:
            self.fail(f"Minimal valid exercise failed validation: {e.message}")
    
    def test_missing_required_properties(self):
        """Test that missing required properties cause validation errors."""
        required_props = ['id', 'name', 'description', 'instructions', 'timings', 'cycles']
        
        for missing_prop in required_props:
            with self.subTest(missing_property=missing_prop):
                incomplete_exercise = {
                    "id": "test",
                    "name": "Test",
                    "description": "Test description",
                    "instructions": "Test instructions",
                    "timings": {"in": 4, "out": 4},
                    "cycles": 5
                }
                del incomplete_exercise[missing_prop]
                
                with self.assertRaises(ValidationError):
                    self.validator.validate(incomplete_exercise)
    
    def test_invalid_timing_values(self):
        """Test that invalid timing values cause validation errors."""
        base_exercise = {
            "id": "test",
            "name": "Test",
            "description": "Test description",
            "instructions": "Test instructions",
            "timings": {"in": 4, "out": 4},
            "cycles": 5
        }
        
        # Test negative values
        invalid_timings = [
            {"in": -1, "out": 4},  # Negative inhalation
            {"in": 4, "out": -1},  # Negative exhalation
            {"in": 4, "out": 4, "hold": -1},  # Negative hold
            {"in": 4, "out": 4, "holdAfterOut": -1}  # Negative hold after out
        ]
        
        for invalid_timing in invalid_timings:
            with self.subTest(timing=invalid_timing):
                exercise = base_exercise.copy()
                exercise['timings'] = invalid_timing
                
                with self.assertRaises(ValidationError):
                    self.validator.validate(exercise)
    
    def test_invalid_id_format(self):
        """Test that invalid ID formats cause validation errors."""
        base_exercise = {
            "id": "valid-id",
            "name": "Test",
            "description": "Test description",
            "instructions": "Test instructions",
            "timings": {"in": 4, "out": 4},
            "cycles": 5
        }
        
        invalid_ids = [
            "Invalid ID",  # Contains space
            "Invalid_ID",  # Contains underscore
            "Invalid.ID",  # Contains period
            "INVALID-ID",  # Contains uppercase
            "",  # Empty string
            "a" * 101  # Too long
        ]
        
        for invalid_id in invalid_ids:
            with self.subTest(id=invalid_id):
                exercise = base_exercise.copy()
                exercise['id'] = invalid_id
                
                with self.assertRaises(ValidationError):
                    self.validator.validate(exercise)
    
    def test_invalid_category(self):
        """Test that invalid categories cause validation errors."""
        exercise = {
            "id": "test",
            "name": "Test",
            "description": "Test description",
            "instructions": "Test instructions",
            "timings": {"in": 4, "out": 4},
            "cycles": 5,
            "category": "Invalid Category"  # Not in enum
        }
        
        with self.assertRaises(ValidationError):
            self.validator.validate(exercise)
    
    def test_invalid_difficulty(self):
        """Test that invalid difficulties cause validation errors."""
        exercise = {
            "id": "test",
            "name": "Test",
            "description": "Test description",
            "instructions": "Test instructions",
            "timings": {"in": 4, "out": 4},
            "cycles": 5,
            "difficulty": "Expert"  # Not in enum
        }
        
        with self.assertRaises(ValidationError):
            self.validator.validate(exercise)
    
    def test_string_length_limits(self):
        """Test string length validation."""
        base_exercise = {
            "id": "test",
            "name": "Test",
            "description": "Test description",
            "instructions": "Test instructions",
            "timings": {"in": 4, "out": 4},
            "cycles": 5
        }
        
        # Test maximum length violations
        test_cases = [
            ("name", "a" * 201),  # Name too long
            ("description", "a" * 501),  # Description too long
        ]
        
        for field, invalid_value in test_cases:
            with self.subTest(field=field):
                exercise = base_exercise.copy()
                exercise[field] = invalid_value
                
                with self.assertRaises(ValidationError):
                    self.validator.validate(exercise)
    
    def test_missing_timings_required_properties(self):
        """Test that missing required timing properties cause validation errors."""
        base_exercise = {
            "id": "test",
            "name": "Test",
            "description": "Test description",
            "instructions": "Test instructions",
            "cycles": 5
        }
        
        # Missing 'in' timing
        exercise1 = base_exercise.copy()
        exercise1['timings'] = {"out": 4}
        
        with self.assertRaises(ValidationError):
            self.validator.validate(exercise1)
        
        # Missing 'out' timing
        exercise2 = base_exercise.copy()
        exercise2['timings'] = {"in": 4}
        
        with self.assertRaises(ValidationError):
            self.validator.validate(exercise2)


class TestStagesAndRounds(unittest.TestCase):
    """Version 0.2: part-seconds, stages, rounds, open steps, safety and minimum age."""

    @classmethod
    def setUpClass(cls):
        with open(SCHEMA_PATH, 'r') as f:
            cls.validator = Draft202012Validator(json.load(f))

    def exercise(self, **more):
        return {
            "id": "test", "name": "Test", "description": "Test", "instructions": "Test",
            "timings": {"in": 4, "out": 4}, "cycles": 5, **more
        }

    def stage(self, *steps, **more):
        return self.exercise(stages=[{"steps": list(steps), **more}])

    def assertAllowed(self, exercise):
        self.assertEqual([e.message for e in self.validator.iter_errors(exercise)], [])

    def assertRefused(self, exercise):
        self.assertFalse(self.validator.is_valid(exercise))

    def test_part_seconds(self):
        self.assertAllowed(self.exercise(timings={"in": 5.5, "out": 5.5}))
        self.assertRefused(self.exercise(timings={"in": 0, "out": 4}))

    def test_two_inhales_in_one_breath(self):
        self.assertAllowed(self.stage(
            {"type": "in", "seconds": 2}, {"type": "in", "seconds": 1}, {"type": "out", "seconds": 6}, repeat=15))

    def test_a_hold_that_ends_when_the_person_is_ready(self):
        for kind in ("hold", "holdAfterOut", "rest"):
            self.assertAllowed(self.stage({"type": kind, "until": "ready"}))
        for kind in ("in", "out"):
            self.assertRefused(self.stage({"type": kind, "until": "ready"}))

    def test_a_step_is_timed_or_open_never_both_or_neither(self):
        self.assertRefused(self.stage({"type": "hold"}))
        self.assertRefused(self.stage({"type": "hold", "seconds": 15, "until": "ready"}))
        self.assertRefused(self.stage({"type": "hold", "until": "later"}))
        self.assertRefused(self.stage({"type": "hold", "seconds": 0}))
        self.assertRefused(self.stage({"type": "sneeze", "seconds": 1}))

    def test_stages_need_steps(self):
        self.assertRefused(self.exercise(stages=[]))
        self.assertRefused(self.exercise(stages=[{"steps": []}]))
        self.assertRefused(self.stage({"type": "in", "seconds": 2}, repeat=0))

    def test_rounds_safety_and_minimum_age(self):
        self.assertAllowed(self.exercise(rounds=3, safety="Never in or near water.", minimumAge=18))
        for bad in ({"rounds": 0}, {"rounds": 2.5}, {"safety": ""}, {"minimumAge": -1}):
            self.assertRefused(self.exercise(**bad))

    def test_the_wim_hof_example_has_its_hold_in_the_data(self):
        with open(EXAMPLES_PATH / "wim-hof-basic.breath", 'r') as f:
            example = json.load(f)
        steps = [s for stage in example["stages"] for s in stage["steps"]]
        self.assertIn({"type": "holdAfterOut", "until": "ready"}, steps)
        self.assertIn({"type": "hold", "seconds": 15}, steps)
        self.assertEqual(example["rounds"], 3)
        self.assertIn("water", example["safety"])


def run_tests():
    """Run all tests and return results."""
    # Create test suite
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    
    # Add test classes
    suite.addTests(loader.loadTestsFromTestCase(TestBreathworkSchema))
    suite.addTests(loader.loadTestsFromTestCase(TestBreathworkExamples))
    suite.addTests(loader.loadTestsFromTestCase(TestBreathworkSchemaValidation))
    suite.addTests(loader.loadTestsFromTestCase(TestStagesAndRounds))
    
    # Run tests
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    return result.wasSuccessful()


if __name__ == "__main__":
    success = run_tests()
    sys.exit(0 if success else 1)
