import { Component, ElementRef, OnInit, OnDestroy, HostListener } from '@angular/core';
import { NavigationEnd, Router } from '@angular/router';
import { Subscription } from 'rxjs';
import { ReperService } from '../services/reper.service';
import { ManagerService } from '../services/manager.service';
import { MutantCycle } from '../model/MutantCycle';
import { Mutant } from '../model/Mutant';
import { Operator } from '../model/OperatorFamily';
import { QProgram } from '../model/QProgram';
import { QCircuit } from '../model/QCircuit';
import { ExecConfiguration } from '../model/ExecConfiguration';
import { QumugenService } from '../services/qumugen.service';
import { DomSanitizer, SafeResourceUrl } from '@angular/platform-browser';
import { Project } from '../model/Project';
import { UserService } from '../services/user.service';
import { ThemeService } from '../services/theme.service';
import { environment } from 'src/environments/environment';


@Component({
  selector: 'app-side-bar',
  templateUrl: './side-bar.component.html',
  styleUrls: ['./side-bar.component.css']
})
export class SideBarComponent implements OnInit, OnDestroy {

  url?: SafeResourceUrl;

  menuAbierto = false;
  mostrarInicio = true;
  // circuits: Project[] = []; // Removed: using getter from ManagerService
  expandedCircuits: Set<string> = new Set();
  expandedProjects: Set<string> = new Set();
  loading = false;
  private subs = new Subscription();
  isCreatingProject = false; // Protección contra doble-click (público para el template)

  private subscriptions: Subscription = new Subscription();

  constructor(
    private router: Router,
    private el: ElementRef,
    private reperService: ReperService,
    private manager: ManagerService,
    private qumugen: QumugenService,
    public sanitizer: DomSanitizer,
    private userService: UserService,
    private themeService: ThemeService
  ) {
    this.router.events.subscribe(event => {
      if (event instanceof NavigationEnd) {
        this.mostrarInicio = this.router.url === '/home';
      }
    });
  }

  ngOnInit(): void {
    this.manager.sidebarExpanded = this.menuAbierto;

    // Suscribirse a cambios en el proyecto seleccionado
    this.subs.add(
      this.manager.selectedProject$.subscribe((project) => {
        if (project) {
          // Si el proyecto no está en la lista (ej. creado nuevo), agregarlo
          const exists = this.circuits.some(c => c.id === project.id);
          if (!exists) {
            // Re-load circuits to ensure sync or push to manager
            // For now, assuming manager handles the list state
          }
          if (project.name) {
            this.expandedCircuits.add(project.name);
          }
        }
      })
    );

    // Suscribirse a eliminación de proyectos
    this.subs.add(
      this.manager.projectDeleted$.subscribe((projectId) => {
        // Removed this.loadCircuitsFromService(); to prevent unnecessary network request
        // array updates are handled by ManagerService natively.
      })
    );
  }

  get circuits(): Project[] {
    return this.manager.projects;
  }

  toggleMenu() {
    this.menuAbierto = !this.menuAbierto;
    this.manager.sidebarExpanded = this.menuAbierto;
  }

  createNewCircuit() {
    if (this.isCreatingProject) {
      return;
    }
    this.isCreatingProject = true;

    setTimeout(() => {
      let circuit = new Project(crypto.randomUUID(), "Project" + (this.circuits.length + 1));
      this.manager.setNewselectedProject(circuit);
      this.isCreatingProject = false;
      this.router.navigate(['/project', circuit.id]);
    }, 500);
  }

  toggleCircuit(circuitId: string): void {
    if (this.expandedCircuits.has(circuitId)) {
      this.expandedCircuits.delete(circuitId);
    } else {
      this.expandedCircuits.add(circuitId);
    }
  }

  toggleProject(projectKey: string): void {
    if (this.expandedProjects.has(projectKey)) {
      this.expandedProjects.delete(projectKey);
    } else {
      this.expandedProjects.add(projectKey);
    }
  }

  isCircuitExpanded(circuitId: string): boolean {
    return this.expandedCircuits.has(circuitId);
  }

  isProjectExpanded(projectKey: string): boolean {
    return this.expandedProjects.has(projectKey);
  }

  isCircuitSelected(circuit: Project): boolean {
    // Exact match for project route
    return this.router.isActive(`/project/${circuit.id}`, { paths: 'exact', queryParams: 'ignored', fragment: 'ignored', matrixParams: 'ignored' });
  }

  isMutantCycleSelected(cycle: MutantCycle, project: Project): boolean {
    // Exact match for cycle route
    return this.router.isActive(`/project/${project.id}/cycle/${cycle.id}`, { paths: 'exact', queryParams: 'ignored', fragment: 'ignored', matrixParams: 'ignored' });
  }

  isMutantSelected(mutant: Mutant, cycle: MutantCycle, project: Project): boolean {
    // Exact match for mutant route
    return this.router.isActive(`/project/${project.id}/cycle/${cycle.id}/mutant/${mutant.mutantIndex}`, { paths: 'exact', queryParams: 'ignored', fragment: 'ignored', matrixParams: 'ignored' });
  }

  deleteMutantCycle(cycle: MutantCycle, project: Project): void {
    if (!project.id || cycle.id === undefined) return;

    this.manager.openConfirmationModal({
      title: 'Delete Mutant Cycle',
      message: `Are you sure you want to delete this mutant cycle? This action cannot be undone.`,
      confirmText: 'Delete',
      cancelText: 'Cancel',
      type: 'danger',
      onConfirm: () => {
        this.loading = true;
        this.reperService.deleteMutantCycle(project.id!, cycle.id!).subscribe({
          next: () => {
            // Remove the cycle locally
            project.mutantCycles = project.mutantCycles.filter(c => c.id !== cycle.id);
            // Save removed cycle to local cache
            this.manager.cacheProjectLocally(project);
            // If the deleted cycle was selected, navigate to the project
            if (this.isMutantCycleSelected(cycle, project)) {
              this.router.navigate(['/project', project.id]);
            }
            this.loading = false;
          },
          error: (err) => {
            console.error('Error deleting mutant cycle:', err);
            this.loading = false;
          }
        });
      }
    });
  }

  duplicateMutantCycle(cycle: MutantCycle, project: Project): void {
    if (!project.id || cycle.id === undefined) return;

    this.manager.openConfirmationModal({
      title: 'Duplicate Mutant Cycle',
      message: 'Are you sure you want to duplicate this mutant cycle? An identical cycle with pending results will be created.',
      confirmText: 'Duplicate',
      type: 'info',
      onConfirm: () => {
        // Deep clone mutants array
        const clonedMutants: Mutant[] = cycle.mutants.map(m => {
          const newMutant = new Mutant();
          newMutant.id = undefined;
          newMutant.mutantIndex = m.mutantIndex;
          newMutant.mutatedColumn = m.mutatedColumn;
          newMutant.mutatedRow = m.mutatedRow;
          newMutant.mutationOperator = m.mutationOperator;
          newMutant.oracleName = m.oracleName;

          if (m.operator) {
            newMutant.operator = new Operator({
              name: m.operator.name,
              type: m.operator.id,
              enabled: m.operator.enabled,
              description: m.operator.description
            });
          }

          if (m.circuit) {
            const newProgram = new QProgram();
            newProgram.id = crypto.randomUUID();
            newProgram.qubits = m.circuit.qubits;
            newProgram.inputQubits = m.circuit.inputQubits;
            newProgram.outputQubits = m.circuit.outputQubits;
            if (m.circuit.qCircuit) {
              newProgram.qCircuit = new QCircuit(undefined, m.circuit.qCircuit.quirkCode);
            }
            newMutant.circuit = newProgram;
          }

          newMutant.mutantResults = [];
          newMutant.result = undefined;
          return newMutant;
        });

        // Clone execution configuration
        let clonedConfig: ExecConfiguration | undefined;
        if (cycle.execConfiguration) {
          clonedConfig = new ExecConfiguration(cycle.execConfiguration);
          clonedConfig.id = crypto.randomUUID();
          clonedConfig.executionDate = new Date();
        }

        // Create new cycle
        const newCycleId = project.getNextMutantCycleId();
        const newCycle = new MutantCycle(clonedMutants, newCycleId, clonedConfig);
        newCycle.newlyGenerated = true;

        project.mutantCycles.push(newCycle);
        this.manager.markProjectAsModified(project);

        this.router.navigate(['/projects', project.id, 'cycle', newCycleId]);
        this.manager.showNotification('The cycle has been duplicated successfully.', 'success', 3000);
      }
    });
  }

  // Inline editing state: stores the ID of the mutant cycle currently being renamed
  editingCycleId: number | null = null;
  editCycleNameCache: string = "";

  renameMutantCycle(cycle: MutantCycle, project: Project): void {
    if (!project.id || cycle.id === undefined) return;
    this.editingCycleId = cycle.id;
    this.editCycleNameCache = cycle.name || `Mutant Cycle ${cycle.id}`;
  }

  saveMutantCycleName(cycle: MutantCycle, project: Project): void {
    if (!project.id || cycle.id === undefined || this.editingCycleId !== cycle.id) return;

    const newName = this.editCycleNameCache.trim();
    if (newName !== "" && newName !== cycle.name) {
      cycle.name = newName;
      this.manager.markProjectAsModified(project);
    }
    this.editingCycleId = null;
  }

  cancelRename(): void {
    this.editingCycleId = null;
  }

  selectCircuit(circuit: Project): void {
    this.router.navigate(['/project', circuit.id]);
  }

  selectMutant(mutant: Mutant, mutantCycle: MutantCycle, project: Project): void {
    this.router.navigate(['/project', project.id, 'cycle', mutantCycle.id, 'mutant', mutant.mutantIndex]);
  }

  selectMutantCycle(mutantCycle: MutantCycle, project: Project): void {
    this.router.navigate(['/project', project.id, 'cycle', mutantCycle.id]);
  }

  getProjectKey(circuitId: string, projectId: number): string {
    return `${circuitId}_${projectId}`;
  }

  ngAfterViewInit() {
    const observer = new IntersectionObserver((entries) => {
      entries.forEach(entry => {
        if (entry.isIntersecting) {
          entry.target.classList.add('show');
        }
      });
    }, {
      threshold: 0.2 // Aparece cuando el 20% del elemento es visible
    });

    const hiddenElements = this.el.nativeElement.querySelectorAll('.fade-in');
    hiddenElements.forEach((el: any) => observer.observe(el));
  }

  onActivate() {
    this.mostrarInicio = false;
  }

  goToHome() {
    this.router.navigate(['/']);
  }

  ngOnDestroy(): void {
    // Limpiar suscripciones para evitar memory leaks
    this.subscriptions.unsubscribe();
    this.subs.unsubscribe();
  }

  // User / Theme Methods
  toggleTheme(): void {
    this.themeService.toggleTheme();
  }
}