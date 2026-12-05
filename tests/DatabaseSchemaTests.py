#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Cumulative diagram reader/artifact tests; no renderer, SQL or network."""
import importlib.util
import json
from pathlib import Path
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location('schema', ROOT / 'docs/diagrams/GenerateDatabaseSchema.py')
SCHEMA = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(SCHEMA)


class DatabaseSchemaTests(unittest.TestCase):
   def setUp(self):
      self.sources = [p.read_text(encoding="utf-8") for p in SCHEMA.MIGRATIONS]
      self.tables = SCHEMA.parseMigrations(self.sources)

   def testCumulativeKeysAndNullability(self):
      self.assertEqual(len(self.tables), 16)
      for name in ['CommandRecord', 'LocalChange']:
         columns = {c['name']: c for c in self.tables[name]['columns']}
         for field in ['taskId', 'pillarId', 'projectId', 'objectiveId', 'contextId', 'allocationId']:
            self.assertTrue(columns[field]['nullable'])
            self.assertIn('FK', columns[field]['keys'])
      self.assertNotIn('commandTask', [k[0] for k in self.tables['CommandRecord']['foreignKeys']])
      self.assertIn('commandTaskV2', [k[0] for k in self.tables['CommandRecord']['foreignKeys']])
      self.assertNotIn('commandPayload', [k[0] for k in self.tables['CommandRecord']['checks']])

   def testUnsupportedSyntaxFails(self):
      for statement in ['TRUNCATE Task;', 'ALTER TABLE Task DROP COLUMN nonexistent;', 'SELECT 1;']:
         with self.assertRaises(ValueError):
            SCHEMA.parseMigrations(self.sources + [statement])
      with self.assertRaises(ValueError):
         SCHEMA.splitSql("CREATE TABLE Broken (name VARCHAR(2);", ';')

   def testRegistriesMatchSourceVersions(self):
      sources = [path.read_text(encoding="utf-8") for path in SCHEMA.MIGRATIONS]
      expected = {str(version): SCHEMA.parseMigrations(sources[:version]) for version in [1, 2]}
      self.assertEqual(json.loads((SCHEMA.MIGRATIONS[0].parent / 'SchemaManifest.json').read_text(encoding="utf-8")), json.loads(json.dumps(expected)))

   def testSchema3SpecificKeys(self):
      registry = json.loads((SCHEMA.MIGRATIONS[2].parent / 'Schema3Manifest.json').read_text(encoding="utf-8"))
      legacy = SCHEMA.parseMigrations(self.sources[:3])
      self.assertEqual(registry, json.loads(json.dumps({'3': legacy})))
      self.assertNotIn('TaskDayDisposition', legacy)
      columns = {item['name']: item for item in legacy['Task']['columns']}
      self.assertFalse(columns['taskType']['nullable'])
      self.assertIn("DEFAULT 'consumable'", columns['taskType']['modifiers'])
      self.assertTrue(columns['dueDate']['nullable'])
      self.assertEqual(columns['dueDate']['type'], 'DATE')
      self.assertIn(('taskContextOneLive', ['datasetId', 'liveTaskId']), legacy['TaskContext']['uniqueKeys'])
      self.assertIn(('workCorrection', ['datasetId', 'taskId', 'correctsEntryId'], 'WorkEntry', ['datasetId', 'taskId', 'id']),
                    self.tables['WorkEntry']['foreignKeys'])

   def testSchema4RetirementAndCompositeRelationships(self):
      manifest = SCHEMA.MIGRATIONS[3].parent / 'Schema4Manifest.json'
      self.assertEqual(json.loads(manifest.read_text(encoding="utf-8")), json.loads(json.dumps({'4': self.tables})))
      legacy = SCHEMA.parseMigrations(self.sources[:3])
      self.assertEqual(self.tables['LegacyTaskContext'], legacy['TaskContext'])
      self.assertNotIn('TaskContext', self.tables)
      columns = {column['name']: column for column in self.tables['Task']['columns']}
      self.assertNotIn('priority', columns)
      self.assertNotIn('manualOrderKey', columns)
      self.assertEqual(columns['dueTime']['type'], 'TIME(3)')
      for name in ['dueTime', 'dueTimeMode', 'dueTimeZone']:
         self.assertTrue(columns[name]['nullable'])
      for table, key, source in [('Allocation', 'allocationReplacement', 'replacesAllocationId'),
                                 ('WorkEntry', 'workAllocation', 'allocationId')]:
         self.assertIn((key, ['datasetId', 'taskId', source], 'Allocation', ['datasetId', 'taskId', 'id']),
                       self.tables[table]['foreignKeys'])

   def testSchema4GeneratedAndHistoricalStateContract(self):
      allocation = self.tables['Allocation']
      self.assertIn(('allocationOngoing', ['datasetId', 'taskId', 'contextId', 'scheduledDayNumber', 'ongoingKey']),
                    allocation['uniqueKeys'])
      self.assertIn(('allocationContextlessOngoing', ['datasetId', 'taskId', 'scheduledDayNumber', 'contextlessOngoingKey']),
                    allocation['uniqueKeys'])
      generated = {column['name']: column['modifiers'] for column in allocation['columns']}
      for field in ('ongoingKey', 'contextlessOngoingKey'):
         self.assertIn("allocationStatus IN ('allocated','unallocated') THEN 1 ELSE NULL", generated[field])
         self.assertIn('deletedAt IS NULL', generated[field])
      self.assertIn('contextId IS NULL', generated['contextlessOngoingKey'])
      self.assertIn('scheduledDate IS NULL THEN 0', generated['scheduledDayNumber'])
      checks = dict(allocation['checks'])
      self.assertIn("resolvedDateSource IN ('none','unknown')", checks['allocationState'])
      preferences = self.tables['UserPreference']
      for key in (
         ('preferenceActiveDataset', ['userId', 'datasetId', 'preferenceKey', 'activeKey']),
         ('preferenceActiveApplication', ['userId', 'applicationId', 'preferenceKey', 'activeKey']),
         ('preferenceActiveUser', ['userId', 'preferenceKey', 'activeUserScopeKey']),
      ):
         self.assertIn(key, preferences['uniqueKeys'])
      field = next(column for column in preferences['columns'] if column['name'] == 'activeUserScopeKey')
      self.assertTrue(field['nullable'])
      self.assertIn('datasetId IS NULL AND applicationId IS NULL AND deletedAt IS NULL', field['modifiers'])
      self.assertIn('Dataset ||--o| DatasetPlanning : "FK planningDataset"', SCHEMA.mermaidDiagram(self.tables))

   def testCheckIsIndependentOfWindowsDefaultEncoding(self):
      readText = Path.read_text
      def readWithLegacyDefault(path, *arguments, **options):
         options.setdefault('encoding', 'cp1252')
         return readText(path, *arguments, **options)
      # Exercise the real checker with Windows-style implicit text decoding.
      with patch.object(Path, 'read_text', readWithLegacyDefault), \
           patch('sys.argv', ['GenerateDatabaseSchema.py', '--check']):
         SCHEMA.main()

   def testArtifactsMatchCumulativeSource(self):
      self.assertEqual((SCHEMA.DIRECTORY / 'DatabaseSchema.md').read_text(encoding="utf-8"), SCHEMA.markdown(self.tables))
      SCHEMA.validateArtifacts(self.tables, (SCHEMA.DIRECTORY / 'DatabaseSchema.svg').read_text(encoding="utf-8"))


if __name__ == '__main__':
   unittest.main()
